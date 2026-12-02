import { Controller, Get, Post, Body, Patch, Param, Delete } from '@nestjs/common';
import { FinalGeneratedSpecialScheduledService } from './final_generated_special_scheduled.service';
import { CreateFinalGeneratedSpecialScheduledDto } from './dto/create-final_generated_special_scheduled.dto';
import { UpdateFinalGeneratedSpecialScheduledDto } from './dto/update-final_generated_special_scheduled.dto';

@Controller('final-generated-special-scheduled')
export class FinalGeneratedSpecialScheduledController {
  constructor(private readonly finalGeneratedSpecialScheduledService: FinalGeneratedSpecialScheduledService) {}

  @Post()
  create(@Body() createFinalGeneratedSpecialScheduledDto: CreateFinalGeneratedSpecialScheduledDto) {
    return this.finalGeneratedSpecialScheduledService.create(createFinalGeneratedSpecialScheduledDto);
  }

  @Get()
  findAll() {
    return this.finalGeneratedSpecialScheduledService.findAll();
  }

  @Get(':id')
  findOne(@Param('id') id: string) {
    return this.finalGeneratedSpecialScheduledService.findOne(+id);
  }

  @Patch(':id')
  update(@Param('id') id: string, @Body() updateFinalGeneratedSpecialScheduledDto: UpdateFinalGeneratedSpecialScheduledDto) {
    return this.finalGeneratedSpecialScheduledService.update(+id, updateFinalGeneratedSpecialScheduledDto);
  }

  @Delete(':id')
  remove(@Param('id') id: string) {
    return this.finalGeneratedSpecialScheduledService.remove(+id);
  }
}
