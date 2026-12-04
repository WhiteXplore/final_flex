import { Injectable, BadRequestException } from '@nestjs/common';

import { InjectRepository } from '@nestjs/typeorm';
import { Repository } from 'typeorm';

import { UnscheduledMeetingsSpecial } from './entities/unscheduled_meetings_special.entity';

import { CreateUnscheduledMeetingsSpecialDto } from './dto/create-unscheduled_meetings_special.dto';

import { UpdateUnscheduledMeetingsSpecialDto } from './dto/update-unscheduled_meetings_special.dto';

@Injectable()
export class UnscheduledMeetingsSpecialService {
  constructor(
    @InjectRepository(UnscheduledMeetingsSpecial)
    private readonly repository: Repository<UnscheduledMeetingsSpecial>,
  ) {}

  // ==========================================
  // SAVE A SINGLE SPECIAL MEETING
  // ==========================================
  async createOne(createDto: CreateUnscheduledMeetingsSpecialDto) {
    const meeting = this.repository.create(createDto);

    return await this.repository.save(meeting);
  }

  // ==========================================
  // SAVE MULTIPLE SPECIAL MEETINGS
  // ==========================================
  async create(
    createDtos: CreateUnscheduledMeetingsSpecialDto[],
    override = false,
    restore = false,
  ) {
    if (!Array.isArray(createDtos) || !createDtos.length) {
      return {
        success: false,
        message: 'No unscheduled special meetings provided',
      };
    }

    const { school_year, semester } = createDtos[0];

    // ==========================================
    // RESTORE FROM CANCEL
    // ==========================================
    if (restore) {
      const meetings: UnscheduledMeetingsSpecial[] = [];

      for (const dto of createDtos) {
        const meetingData: any = {
          ...dto,
        };

        // Do not restore the old database ID.
        // Let PrimaryGeneratedColumn generate a new ID.
        delete meetingData.id;

        const meeting = new UnscheduledMeetingsSpecial();

        Object.assign(meeting, meetingData);

        meetings.push(meeting);
      }

      await this.repository.save(meetings);

      return {
        success: true,
        restored: meetings.length,
      };
    }

    // ==========================================
    // NORMAL BULK SAVE
    // ==========================================
    const existingCount = await this.repository.count({
      where: {
        school_year,
        semester,
      },
    });

    if (existingCount > 0 && !override) {
      return {
        exists: true,
        school_year,
        semester,
      };
    }

    // ==========================================
    // OVERRIDE EXISTING SPECIAL MEETINGS
    // ==========================================
    if (existingCount > 0 && override) {
      await this.repository.delete({
        school_year,
        semester,
      });
    }

    // ==========================================
    // SAVE NEW SPECIAL MEETINGS
    // ==========================================
    const meetings = this.repository.create(createDtos);

    await this.repository.save(meetings);

    return {
      success: true,
      saved: meetings.length,
    };
  }

  // ==========================================
  // GET ALL SPECIAL MEETINGS
  // ==========================================
  async findAll() {
    return await this.repository.find({
      order: {
        created_at: 'DESC',
      },
    });
  }

  // ==========================================
  // GET ONE SPECIAL MEETING
  // ==========================================
  async findOne(id: number) {
    return await this.repository.findOne({
      where: {
        id,
      },
    });
  }

  // ==========================================
  // UPDATE SPECIAL MEETING
  // ==========================================
  async update(id: number, updateDto: UpdateUnscheduledMeetingsSpecialDto) {
    const result = await this.repository.update(id, updateDto);

    if (!result.affected) {
      throw new BadRequestException(
        `Unscheduled special meeting with ID ${id} not found`,
      );
    }

    return this.findOne(id);
  }

  // ==========================================
  // DELETE SPECIAL MEETING
  // ==========================================
  async remove(id: number) {
    const meeting = await this.findOne(id);

    if (!meeting) {
      throw new BadRequestException(
        `Unscheduled special meeting with ID ${id} not found`,
      );
    }

    return await this.repository.remove(meeting);
  }
}
