import {
  Injectable,
  NotFoundException,
  ConflictException,
  BadRequestException,
} from '@nestjs/common';

import { InjectRepository } from '@nestjs/typeorm';
import { Repository, Not } from 'typeorm';

import { GenerationSetting } from './entities/generation_setting.entity';

import { CreateGenerationSettingDto } from './dto/create-generation_setting.dto';
import { UpdateGenerationSettingDto } from './dto/update-generation_setting.dto';

@Injectable()
export class GenerationSettingsService {
  constructor(
    @InjectRepository(GenerationSetting)
    private readonly generationSettingRepository: Repository<GenerationSetting>,
  ) {}

  // CREATE
  async create(dto: CreateGenerationSettingDto) {
    const existing = await this.generationSettingRepository.findOne({
      where: {
        school_year: dto.school_year,
        semester: dto.semester,
      },
    });

    if (existing) {
      throw new ConflictException(
        'Generation settings already exist for this school year and semester.',
      );
    }

    this.validateTimeRange(dto.start_hour, dto.end_hour);

    if (dto.is_active) {
      await this.generationSettingRepository.update(
        { is_active: true },
        { is_active: false },
      );
    }

    const newSetting = this.generationSettingRepository.create(dto);

    return this.generationSettingRepository.save(newSetting);
  }

  // GET ALL
  async findAll() {
    return this.generationSettingRepository.find({
      order: {
        school_year: 'DESC',
        semester: 'ASC',
      },
    });
  }

  // GET ONE
  async findOne(id: number) {
    const setting = await this.generationSettingRepository.findOne({
      where: { id },
    });

    if (!setting) {
      throw new NotFoundException(
        `Generation setting with ID ${id} not found.`,
      );
    }

    return setting;
  }

  // GET ACTIVE SETTINGS
  async findActive(schoolYear: string, semester: number) {
    const setting = await this.generationSettingRepository.findOne({
      where: {
        school_year: schoolYear,
        semester,
        is_active: true,
      },
    });

    if (!setting) {
      throw new NotFoundException(
        `No active generation settings found for ${schoolYear}, semester ${semester}.`,
      );
    }

    return setting;
  }

  // UPDATE
  async update(id: number, dto: UpdateGenerationSettingDto) {
    const setting = await this.findOne(id);

    this.validateTimeRange(
      dto.start_hour ?? setting.start_hour,
      dto.end_hour ?? setting.end_hour,
    );

    if (dto.school_year !== undefined || dto.semester !== undefined) {
      const existing = await this.generationSettingRepository.findOne({
        where: {
          school_year: dto.school_year ?? setting.school_year,
          semester: dto.semester ?? setting.semester,
          id: Not(id),
        },
      });

      if (existing) {
        throw new ConflictException(
          'Another configuration already exists for this school year and semester.',
        );
      }
    }

    if (dto.is_active === true) {
      await this.generationSettingRepository.update(
        { is_active: true, id: Not(id) },
        { is_active: false },
      );
    }

    Object.assign(setting, dto);

    return this.generationSettingRepository.save(setting);
  }

  // ACTIVATE CONFIGURATION
  async activate(id: number) {
    await this.findOne(id);

    await this.generationSettingRepository.manager.transaction(
      async (manager) => {
        const repository = manager.getRepository(GenerationSetting);

        await repository.update({ is_active: true }, { is_active: false });

        await repository.update({ id }, { is_active: true });
      },
    );

    return this.findOne(id);
  }

  // DELETE
  async remove(id: number) {
    const setting = await this.findOne(id);

    if (setting.is_active) {
      throw new ConflictException(
        'Cannot delete an active generation setting.',
      );
    }

    await this.generationSettingRepository.remove(setting);

    return {
      message: 'Generation setting deleted successfully.',
    };
  }

  // VALIDATION
  private validateTimeRange(startHour?: number, endHour?: number) {
    if (
      startHour !== undefined &&
      endHour !== undefined &&
      startHour >= endHour
    ) {
      throw new BadRequestException('End hour must be later than start hour.');
    }
  }
}
